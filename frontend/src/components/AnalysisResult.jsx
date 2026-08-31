import styled from "styled-components";

const AnalysisResult = ({ data }) => {
    if (!data) {
        return null;
    }

    const confidencePercent = Math.round(data.confidence * 100);

    return (
        <Container>
            <TopArea>
                <div>
                    <SectionLabel>AI ANALYSIS</SectionLabel>

                    <FoodName>
                        {data.food_name}
                    </FoodName>

                    <Description>
                        업로드한 이미지를 AI가 분석한 결과입니다.
                    </Description>
                </div>

                <ConfidenceBadge>
                    {confidencePercent}%
                </ConfidenceBadge>
            </TopArea>

            <Divider />

            <InfoGrid>
                <InfoCard>
                    <IconBox>01</IconBox>

                    <InfoContent>
                        <Label>검색 카테고리</Label>
                        <Value>{data.matched_category}</Value>
                    </InfoContent>
                </InfoCard>

                <InfoCard>
                    <IconBox>02</IconBox>

                    <InfoContent>
                        <Label>AI 신뢰도</Label>

                        <ConfidenceRow>
                            <Value>{confidencePercent}%</Value>

                            <ProgressBar>
                                <Progress
                                    $value={confidencePercent}
                                />
                            </ProgressBar>
                        </ConfidenceRow>
                    </InfoContent>
                </InfoCard>
            </InfoGrid>

            <ReasonCard>
                <ReasonHeader>
                    <ReasonNumber>03</ReasonNumber>

                    <Label>AI 판단 이유</Label>
                </ReasonHeader>

                <Reason>
                    {data.reason}
                </Reason>
            </ReasonCard>
        </Container>
    );
};

export default AnalysisResult;


/* ===========================
   Styled Components
=========================== */

const Container = styled.section`
  width: 100%;

  padding: 30px;

  box-sizing: border-box;

  background: #171a21;

  border: 1px solid #292e39;
  border-radius: 18px;

  color: #f8fafc;

  box-shadow:
    0 12px 35px rgba(0, 0, 0, 0.2);
`;


const TopArea = styled.div`
  display: flex;

  justify-content: space-between;
  align-items: center;

  gap: 20px;
`;


const SectionLabel = styled.div`
  margin-bottom: 10px;

  color: #818cf8;

  font-size: 12px;
  font-weight: 700;

  letter-spacing: 1.5px;
`;


const FoodName = styled.h2`
  margin: 0;

  color: #ffffff;

  font-size: 34px;
  font-weight: 700;
`;


const Description = styled.p`
  margin: 8px 0 0;

  color: #8b93a1;

  font-size: 14px;
`;


const ConfidenceBadge = styled.div`
  min-width: 74px;
  height: 74px;

  display: flex;
  align-items: center;
  justify-content: center;

  border-radius: 50%;

  background: #222634;

  border: 2px solid #6366f1;

  color: #a5b4fc;

  font-size: 19px;
  font-weight: 700;
`;


const Divider = styled.div`
  width: 100%;
  height: 1px;

  margin: 26px 0;

  background: #292e39;
`;


const InfoGrid = styled.div`
  display: grid;

  grid-template-columns:
    repeat(2, minmax(0, 1fr));

  gap: 14px;

  @media (max-width: 700px) {
    grid-template-columns: 1fr;
  }
`;


const InfoCard = styled.div`
  display: flex;
  align-items: center;

  gap: 15px;

  min-height: 85px;

  padding: 18px;

  background: #1e222c;

  border: 1px solid #2b303c;
  border-radius: 13px;

  transition: 0.2s;

  &:hover {
    border-color: #3d4352;
    transform: translateY(-2px);
  }
`;


const IconBox = styled.div`
  width: 38px;
  height: 38px;

  flex-shrink: 0;

  display: flex;
  justify-content: center;
  align-items: center;

  background: #292d3d;

  border-radius: 10px;

  color: #818cf8;

  font-size: 12px;
  font-weight: 700;
`;


const InfoContent = styled.div`
  width: 100%;
`;


const Label = styled.div`
  margin-bottom: 7px;

  color: #7f8795;

  font-size: 12px;
  font-weight: 500;
`;


const Value = styled.div`
  color: #f1f5f9;

  font-size: 18px;
  font-weight: 600;
`;


const ConfidenceRow = styled.div`
  display: flex;
  align-items: center;

  gap: 15px;
`;


const ProgressBar = styled.div`
  flex: 1;

  height: 6px;

  overflow: hidden;

  background: #303541;

  border-radius: 10px;
`;


const Progress = styled.div`
  width: ${({ $value }) => `${$value}%`};
  height: 100%;

  background: #6366f1;

  border-radius: 10px;

  transition: width 0.5s ease;
`;


const ReasonCard = styled.div`
  margin-top: 14px;

  padding: 20px;

  background: #1e222c;

  border: 1px solid #2b303c;
  border-radius: 13px;
`;


const ReasonHeader = styled.div`
  display: flex;
  align-items: center;

  gap: 10px;

  margin-bottom: 12px;
`;


const ReasonNumber = styled.div`
  width: 28px;
  height: 28px;

  display: flex;
  justify-content: center;
  align-items: center;

  background: #292d3d;

  border-radius: 7px;

  color: #818cf8;

  font-size: 10px;
  font-weight: 700;
`;


const Reason = styled.p`
  margin: 0;

  color: #c4cad4;

  font-size: 14px;

  line-height: 1.7;
`;